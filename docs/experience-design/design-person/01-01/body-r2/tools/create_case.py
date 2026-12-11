#!/usr/bin/env python3
"""Export one BODY-R2 case without regenerating the saved collection.

Exact saved cases are copied byte-for-byte. New parameters produce one set of
measurement/T/seat (or supine) files, which are inspected before export.
Numeric validation is not visual approval or formal adoption.

Examples (run from body-r2):
  python tools/create_case.py --case-id F-lean-bust-large --output /tmp/lean-bust
  python tools/create_case.py --sex F --age 25 --parameters '{"muscle":0.2,"flesh":0.4}' --output /tmp/custom-body

An existing destination is never overwritten. Only that new destination is
exported; the fixed v16/v17 sources, BODY-R1 and BODY-R2 case files are inputs.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import re
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np

import review_rules as rules
import verify_review as independent

EDITION = Path(__file__).resolve().parents[1]
BASE = EDITION.parent / 'body-r1'
VERSION = 'P01-01-BODY-R2'


class RejectedCase(ValueError):
    pass


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def normalize(parameters):
    return {name: float(value) for name, value in parameters.items() if value != 0}


def validate_parameters(sex, age, parameters):
    if sex not in ('M', 'F'):
        raise RejectedCase('--sex M or F is required for a new parameter request')
    if not math.isfinite(age) or not 0 <= age <= 100:
        raise RejectedCase('age must be finite and within [0,100]')
    if not isinstance(parameters, dict):
        raise RejectedCase('--parameters must be a JSON object')
    unknown = set(parameters)-set(rules.AXES)
    if unknown:
        raise RejectedCase('unknown axes: ' + ', '.join(sorted(unknown)))
    for name, value in parameters.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise RejectedCase('axis must be a JSON number: ' + name)
        if not math.isfinite(value) or not -1 <= value <= 1:
            raise RejectedCase('axis must be finite and within [-1,1]: ' + name)
    if parameters.get('bust', 0) and (sex != 'F' or age != 25):
        raise RejectedCase('nonzero bust is currently specified only for female age 25')


def protected_sources():
    paths = [independent.geometry.source_path(sex, pose)
             for sex in ('M', 'F') for pose in ('open', 'relaxed_down')]
    paths += [BASE / 'models' / f'{sex}-standard__{pose}.bbmodel'
              for sex in ('M', 'F') for pose in ('measurement', 'T')]
    return {str(path.relative_to(independent.REPO)): independent.digest(path) for path in paths}


def candidate_allowances(case):
    """Classification caps only; never add permissions to the saved manifest."""
    values = copy.deepcopy(independent.load(BASE / 'data/cases.json')['collision_allowances'])
    scale = independent.age_scale(case['sex'], case['age'], 'limb')
    # The finite resting-contact family study covers only the adult 25 anchor.
    # Other ages do not silently inherit those new exceptions.
    if case['age'] == 25:
        values.extend([
            {'sex': case['sex'], 'case_ids': [case['id']], 'poses': ['measurement'],
             'pairs': [['abdomen', 'arm_R_upper'], ['abdomen', 'arm_L_upper']],
             'max_sat_overlap_u': .25*scale,
             'reason': 'Candidate classification only; any use of this cap requires visual review.'},
            {'sex': case['sex'], 'case_ids': [case['id']], 'poses': ['measurement'],
             'pairs': [['arm_R_lower', 'leg_R_thigh'], ['arm_L_lower', 'leg_L_thigh']],
             'max_sat_overlap_u': .15*scale,
             'reason': 'Candidate classification only; not a saved case or animation allowance.'},
        ])
    return values


def resting_pair(parts):
    pair = frozenset(parts)
    for side in ('R', 'L'):
        if pair in (frozenset(('abdomen', 'arm_' + side + '_upper')),
                    frozenset(('arm_' + side + '_lower', 'leg_' + side + '_thigh'))):
            return True
    return False


def export_case(*, output, saved_case_id=None, sex=None, age=25., parameters=None, identifier=None):
    destination = Path(output).expanduser()
    if destination.exists() or destination.is_symlink():
        raise RejectedCase('output already exists; no overwrite: ' + str(destination))
    manifest = independent.load(EDITION / 'data/cases.json')
    known = None
    if saved_case_id is not None:
        if sex is not None or parameters is not None:
            raise RejectedCase('use either --case-id or --sex/--parameters')
        matches = [case for case in manifest['cases'] if case['id'] == saved_case_id]
        if len(matches) != 1:
            raise RejectedCase('unknown saved case ID: ' + saved_case_id)
        known = matches[0]
        sex, age, parameters = known['sex'], known['age'], copy.deepcopy(known['parameters'])
    else:
        parameters = {} if parameters is None else parameters
        validate_parameters(sex, float(age), parameters)
        for case in manifest['cases']:
            if case['sex'] == sex and case['age'] == age and normalize(case['parameters']) == normalize(parameters):
                known = case
                break
    validate_parameters(sex, float(age), parameters)
    identifier = identifier or (known['id'] if known else 'custom-' + sex + '-' + format(age, 'g'))
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}', identifier):
        raise RejectedCase('identifier must be 1-80 ASCII letters/digits/underscore/hyphen/dot')
    source_checks = independent.frozen_inputs()
    if not all(row['pass'] for row in source_checks):
        raise RejectedCase('immutable v16/v17 input hash mismatch')
    before = protected_sources()

    # Staging is kept inside the checkout because the independent audit records
    # repository-relative source paths. It is removed on both success/failure.
    with tempfile.TemporaryDirectory(prefix='.single-case-', dir=EDITION) as scratch:
        staging = Path(scratch)
        (staging / 'models').mkdir()
        case = {'id': known['id'] if known else identifier, 'sex': sex, 'age': float(age),
                'parameters': copy.deepcopy(parameters), 'models': {}}
        original_hashes = {}
        if known:
            for pose, raw in known['models'].items():
                source = independent.resolve(raw)
                relative = f'models/{identifier}__{pose}.bbmodel'
                shutil.copyfile(source, staging / relative)
                case['models'][pose] = relative
                original_hashes[pose] = independent.digest(source)
            allowances = manifest['collision_allowances']
            first = independent.load(staging / next(iter(case['models'].values())))
            layout_folder = BASE if first['resolution']['height'] == 144 else EDITION
            layout = independent.load(layout_folder / 'data/atlas-layout.json')
        else:
            measurement_pose = 'open' if age < 3 else 'relaxed_down'
            raw_models = {}
            raw_models['measurement'], _ = rules.derive(sex, measurement_pose, age, **parameters)
            raw_models['T'], _ = rules.derive(sex, 'open', age, **parameters)
            if age < 3:
                raw_models['supine'] = rules.base.supine_fixture(raw_models['T'])
            else:
                raw_models['seat'] = rules.base.seat_fixture(raw_models['T'])
            layout = independent.load(EDITION / 'data/atlas-layout.json')
            for pose, raw in raw_models.items():
                try:
                    model, _, _ = rules.base.apply_atlas(raw, layout)
                except AssertionError as exception:
                    raise RejectedCase('fixed R2 UV reservation exceeded: ' + str(exception)) from exception
                model['name'] = f'LifeRP {VERSION} {identifier} {pose}'
                model['model_identifier'] = identifier.lower().replace('-', '_') + '_body_r2'
                relative = f'models/{identifier}__{pose}.bbmodel'
                write_json(staging / relative, model)
                case['models'][pose] = relative
            allowances = candidate_allowances(case)

        reviews = []
        dimension_reference = None
        for pose, relative in case['models'].items():
            path = staging / relative
            review = independent.model_review(case, pose, path, allowances)
            review['path'] = relative
            reviews.append(review)
            if not review['pass']:
                raise RejectedCase('geometry/UV rejected: ' + pose + ': ' + '; '.join(review['errors']))
            current = independent.body(independent.load(path))
            if dimension_reference is None:
                dimension_reference = current
            elif any(not np.allclose(independent.size(current[name]), independent.size(dimension_reference[name]),
                                     atol=1e-9, rtol=0) for name in current):
                raise RejectedCase('local dimensions differ between poses')
        copied_exactly = bool(known) and all(independent.digest(staging / relative) == original_hashes[pose]
                                            for pose, relative in case['models'].items())
        if known and not copied_exactly:
            raise RejectedCase('saved reproduction hash mismatch')
        soft_contacts = [{'pose': review['pose'], **row} for review in reviews
                         for row in review['declared_nonadjacent_contacts'] if resting_pair(row['parts'])]
        status = ('REPRODUCED' if known else 'NEEDS_VISUAL_CONTACT' if soft_contacts
                  else 'PASS_NUMERIC_REVIEW_REQUIRED')
        after = protected_sources()
        if before != after:
            raise RejectedCase('immutable source/standard changed during authoring')
        case.update(version=VERSION, exported_id=identifier, source_case_id=known['id'] if known else None,
                    status=status, formal_adoption=False,
                    visual_review=('Exact existing files reproduced; consult the saved review, adoption is unchanged.' if known
                                   else 'Required before use, including silhouette and any resting contacts.'),
                    reference_rules='body-r2/tools/review_rules.py', unit='1 block = 1 m = 16 u')
        exported = {pose: {'path': relative, 'sha256': independent.digest(staging / relative)}
                    for pose, relative in case['models'].items()}
        audit = {'version': VERSION, 'status': status, 'copied_saved_files_exactly': copied_exactly,
                 'models': exported, 'numeric_reviews': reviews, 'resting_contacts_needing_review': soft_contacts,
                 'fixed_sources_and_standard_unchanged': before == after, 'protected_sha256': after,
                 'formal_adoption': False, 'whole_collection_regenerated': False,
                 'input_clamping': False,
                 'scope': 'One requested case only. Saved-body reproduction or numeric authoring check; no motion, engine, medical or adoption approval.'}
        measured = independent.load(staging / case['models']['measurement'])
        measurements = rules.legacy.measurements(measured, sex, age, identifier)
        write_json(staging / 'case.json', case)
        write_json(staging / 'audit.json', audit)
        write_json(staging / 'measurements.json', {'version': VERSION, 'unit': '1m=16u', 'values': [measurements]})
        write_json(staging / 'atlas-layout.json', layout)

        # All rejection paths above leave the requested destination absent.
        # mkdir(exist_ok=False) is a final no-overwrite check against races.
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.mkdir(exist_ok=False)
        for entry in staging.iterdir():
            target = destination / entry.name
            if entry.is_dir():
                shutil.copytree(entry, target)
            else:
                shutil.copyfile(entry, target)
        return {'status': status, 'case_id': identifier, 'source_case_id': case['source_case_id'],
                'model_count': len(case['models']), 'output': str(destination.resolve()),
                'fixed_sources_and_standard_unchanged': True, 'formal_adoption': False,
                'models': exported}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--case-id', help='Copy one exact saved case from data/cases.json')
    parser.add_argument('--sex', choices=('M', 'F'))
    parser.add_argument('--age', type=float, default=25.)
    parser.add_argument('--parameters', help='JSON object of normalized axes; bounds [-1,1]')
    parser.add_argument('--id', dest='identifier', help='Optional safe output filename prefix')
    parser.add_argument('--output', '--out', required=True, type=Path, help='A new directory; overwrite is refused')
    args = parser.parse_args()
    try:
        parameters = json.loads(args.parameters) if args.parameters is not None else None
        result = export_case(output=args.output, saved_case_id=args.case_id, sex=args.sex, age=args.age,
                             parameters=parameters, identifier=args.identifier)
    except (RejectedCase, json.JSONDecodeError, FileExistsError) as exception:
        print(json.dumps({'status': 'REJECTED', 'reason': str(exception), 'exported': False}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

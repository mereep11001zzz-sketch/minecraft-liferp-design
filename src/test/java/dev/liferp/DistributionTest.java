package dev.liferp;

import java.io.FileNotFoundException;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import java.util.jar.JarFile;
import java.util.jar.JarOutputStream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.tomlj.Toml;
import org.tomlj.TomlParseResult;

import static org.junit.jupiter.api.Assertions.*;

final class DistributionTest {
    private static final String DESCRIPTOR = "META-INF/neoforge.mods.toml";

    private static TomlParseResult readDescriptor(JarFile jar) throws IOException {
        var entry = jar.getJarEntry(DESCRIPTOR);
        if (entry == null) {
            throw new FileNotFoundException(DESCRIPTOR);
        }
        try (var input = jar.getInputStream(entry)) {
            return Toml.parse(input);
        }
    }

    @Test
    void builtJarContainsEntrypointAndPinnedMetadata() throws IOException {
        try (var jar = new JarFile(System.getProperty("liferp.jar"))) {
            assertNotNull(jar.getJarEntry("dev/liferp/LifeRP.class"));
            var descriptor = readDescriptor(jar);
            assertFalse(descriptor.hasErrors(), () -> descriptor.errors().toString());

            var mods = descriptor.getArray("mods");
            assertNotNull(mods);
            assertEquals(1, mods.size());
            var mod = mods.getTable(0);
            assertEquals("liferp", mod.getString("modId"));
            assertEquals(System.getProperty("liferp.version"), mod.getString("version"));

            var entries = descriptor.getArray("dependencies.liferp");
            assertNotNull(entries);
            assertEquals(2, entries.size());
            var ranges = new HashMap<String, String>();
            for (int i = 0; i < entries.size(); i++) {
                var dep = entries.getTable(i);
                assertEquals("required", dep.getString("type"));
                assertEquals("BOTH", dep.getString("side"));
                ranges.put(dep.getString("modId"), dep.getString("versionRange"));
            }
            assertEquals(Map.of(
                    "minecraft", "[" + System.getProperty("liferp.minecraft") + "]",
                    "neoforge", "[" + System.getProperty("liferp.neoforge") + "]"), ranges);
        }
    }

    @Test
    void rejectsJarWithoutModDescriptor(@TempDir Path tmp) throws IOException {
        var emptyJar = tmp.resolve("empty.jar");
        try (var output = new JarOutputStream(Files.newOutputStream(emptyJar))) {
            output.finish();
        }
        try (var jar = new JarFile(emptyJar.toFile())) {
            var error = assertThrows(FileNotFoundException.class, () -> readDescriptor(jar));
            assertEquals(DESCRIPTOR, error.getMessage());
        }
    }
}

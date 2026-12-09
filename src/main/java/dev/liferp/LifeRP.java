package dev.liferp;

import com.mojang.logging.LogUtils;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;

@Mod("liferp")
public final class LifeRP {
    public LifeRP(ModContainer container) {
        var info = container.getModInfo();
        LogUtils.getLogger().info("LifeRP loaded: {} {}", info.getModId(), info.getVersion());
    }
}

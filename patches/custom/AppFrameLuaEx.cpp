#include "AppFrame.h"
#include "Config.h"
#include "Core/FileManager.hpp"
#include "GameResource/ResourcePassword.hpp"

#include <spdlog/spdlog.h>
#include <string_view>
#include <vector>

namespace LuaSTGPlus
{
    bool AppFrame::OnLoadLaunchScriptAndFiles()
    {
        // 挂载游戏资源包：脚本包、语言包（未加密）、资源包
        auto& file_manager = GFileManager();
        file_manager.loadFileArchive("scripts.pkg", GetGameName());
        file_manager.loadFileArchive("lang.zip");
        file_manager.loadFileArchive("assets.pkg", GetGameName());

        std::vector<uint8_t> src;
        if (file_manager.loadEx("launch", src)
            && SafeCallScript((char const*)src.data(), src.size(), "launch"))
        {
            spdlog::info("[luastg] 已加载初始化脚本");
            return true;
        }

        spdlog::error("[luastg] 加载初始化脚本失败");
        return false;
    }

    bool AppFrame::OnLoadMainScriptAndFiles()
    {
        std::vector<uint8_t> src;
        if (GFileManager().loadEx("core.lua", src)
            && SafeCallScript((char const*)src.data(), src.size(), "core.lua"))
        {
            spdlog::info("[luastg] 已加载主脚本");
            return true;
        }

        spdlog::error("[luastg] 加载主脚本失败");
        return false;
    }
}

#include "GameResource/ResourcePassword.hpp"

// 本地研究构建：把 key 放在 Custom/LocalKey.h（不纳入版本库），
// 或通过编译选项 -DZZS_LOCAL_KEY="..." 提供。
#if defined(__has_include)
#  if __has_include("LocalKey.h")
#    include "LocalKey.h"
#  endif
#endif

#ifndef ZZS_LOCAL_KEY
#error "No package password is bundled with this source tree. You must obtain the key through a legitimate channel (for example, from a copy of the game you legitimately own) and provide it yourself, either by defining ZZS_LOCAL_KEY or by creating Custom/LocalKey.h. Do not redistribute the key."
#endif

std::string LuaSTGPlus::GetGameName()
{
	return ZZS_LOCAL_KEY;
}

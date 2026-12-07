#!/usr/bin/env python3
"""Create encrypted Lua overrides directing this extracted client to local services."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

from decode_lua import encrypt


def patch_exchange(source: str) -> str:
    query = '"todayBuyGCashCount","lastBuyGCashTime"'
    source = source.replace(query, query + ',"local_unlimited_gold_purchases","local_unlimited_stamina_purchases"', 1)
    anchor = '        local powerInfoS ='
    source = source.replace(anchor, '''        local flags = {"local_unlimited_stamina_purchases", "local_unlimited_gold_purchases"}
        local unlimited = CharInfo.get()[flags[buyType]]
        local function remaining(limit)
            if unlimited then return "∞" end
            return math.max(0, limit-buyCount[buyType]).."/"..limit
        end
        local function powerOffer(index)
            if unlimited then index = math.min(index, #CharInfo.getBuyPowerInfoAllId()) end
            return CharInfo.getBuyPowerInfoByID(index)
        end
        local function goldOffer(index)
            if unlimited then index = math.min(index, #CharInfo.getGoldPointInfoAllId()) end
            return CharInfo.getGoldPointInfoByID(index)
        end
        local function sendPurchase(writer)
            require("src.Net.NetMgr").send(function(msg, data)
                writer(msg, data)
                if unlimited ~= nil then Proto.writeDWORD(msg, buyCount[buyType]) end
            end, {})
        end
''' + anchor, 1)
    for currency, getter, limit, request in (
        ("power", "BuyPower", "buyPower", "BuyPower"),
        ("gold", "GoldPoint", "goldTimes", "BuyGCash"),
    ):
        for offset in ("", "+1"):
            source = source.replace(f"CharInfo.get{getter}InfoByID(buyCount[buyType]{offset})",
                                    f"{currency}Offer(buyCount[buyType]{offset})")
        source = source.replace(f'vipInfo.{limit}-buyCount[buyType].."/"..vipInfo.{limit}',
                                f"remaining(vipInfo.{limit})")
        source = source.replace(f"buyCount[buyType] < vipInfo.{limit}",
                                f"(unlimited or buyCount[buyType] < vipInfo.{limit})")
        source = source.replace(
            f'local LoginSend = require("src.Net.Send.LoginSend")\n                            LoginSend.sendCG_{request}_Req()',
            f"sendPurchase(Proto.writeP_CG_{request}_Req)")
    return (source.replace("if powerInfo.cost <=", "if powerInfo and powerInfo.cost <=")
            .replace("if gCashInfo.jewel <=", "if gCashInfo and gCashInfo.jewel <="))


def patch_calendar_signin(source: str) -> str:
    start = source.index("function CheckViewMgr.show(scene)")
    end = source.index("function CheckViewMgr.open(scene)", start)
    source = source[:start] + '''function CheckViewMgr.show(scene)
    NetInterface.sendWithBlock("GC_LoadSigninData_Ack", function()
        require("src.Net.Send.SigninSend").sendCG_LoadSigninData_Req()
    end, function()
        CheckViewMgr.open(scene)
    end, function(code)
        TipsMgr.showError(scene, code)
    end)
end

''' + source[end:]
    start = source.index("function CheckViewMgr.getCurTime()")
    end = source.index("function CheckViewMgr.setRedPoint()", start)
    source = source[:start] + '''function CheckViewMgr.getCurTime()
    local resetTime = CharInfo.getServerTime() + CharInfo.getServerTimeZone() - 21600
    local today = os.date("!*t", resetTime)
    local monthDays = {31,28,31,30,31,30,31,31,30,31,30,31}
    if today.year % 4 == 0 and (today.year % 100 ~= 0 or today.year % 400 == 0) then
        monthDays[2] = 29
    end
    return {day = today.day, totalday = monthDays[today.month]}
end

''' + source[end:]
    return source.replace("repairTimes = repairTimes + 1",
                          "repairTimes = repairTimes + 1\n                                            table.insert(signinTabel.days, v.id)", 1)


def patch_inherit_error(source: str) -> str:
    return source.replace('end, function ()\n                            StandardTipsMgr.show(1, CocosModuleMgr.createStringWithFormat({"train205", code}))',
                          'end, function(code)\n                            TipsMgr.showError(scene, code)', 1)


def patch_science_reset(source: str) -> str:
    return source.replace("CocosModuleMgr.getDayTimeDiff(timesec, CharInfo.getServerTime())",
                          "CocosModuleMgr.getDayTimeDiff(timesec, CharInfo.getServerTime(), 21600)", 1)


PATCHES = {
    Path("assets/src/GameMgr/Update/UpdateMgr.lua"): (
        'local versionFile  = "version.xml"',
        'server = "http://192.168.240.1:8080/patch/"\nlocal versionFile  = "version.xml"',
    ),
    Path("assets/src/Net/ServerIPMrg.lua"): (
        'return  serverListAddress, worldListAddress , gameServerAddress ,errorReportAddress ,queryPlatformCharacterAddress,queryDeviceCharacterAddress ,isWhiteUserAddress,IS_SERVERLIST_PUBLISH',
        'serverListAddress = "http://192.168.240.1:8080/mxmevoListWorld?channel=android"\n'
        'worldListAddress = serverListAddress\n'
        'gameServerAddress = {{"192.168.240.1",5568}}\n'
        'queryPlatformCharacterAddress = "http://192.168.240.1:8080/mxmevoListUserCharacters"\n'
        'queryDeviceCharacterAddress = "http://192.168.240.1:8080/mxmevoGetCharBriefByDevice"\n'
        'errorReportAddress = "http://192.168.240.1:8080/debug.clientlog"\n'
        'isWhiteUserAddress = "http://192.168.240.1:8080/isWhiteUser?"\n'
        'IS_SERVERLIST_PUBLISH = 1\n'
        'return  serverListAddress, worldListAddress , gameServerAddress ,errorReportAddress ,queryPlatformCharacterAddress,queryDeviceCharacterAddress ,isWhiteUserAddress,IS_SERVERLIST_PUBLISH',
    ),
    Path("assets/src/GameMgr/Common/GameNoticeMgr.lua"): (
        'local urlStr = server.."gamenotice.txt"',
        'local urlStr = "http://192.168.240.1:8080/gamenotice.txt"',
    ),
}

GACHA_VIEW = Path("assets/src/GameMgr/Item/GachaViewMgr.lua")
SERVER_IP = Path("assets/src/Net/ServerIPMrg.lua")
ADVENTURE_MAP = Path("assets/src/GameMgr/Map/SearchingMapMgr.lua")
WORLD_MAP = Path("assets/src/GameMgr/Map/WorldMapMgr.lua")
WORLD_MAP_AWARDS = Path("assets/src/GameMgr/Map/WorldMapAwardsMgr.lua")
PET_EDUCATION = Path("assets/src/GameMgr/Pet/PetEducationMgr.lua")
PET_EVOLUTION_ELIGIBILITY = Path("assets/src/GameMgr/Pet/PetEducationMgrC.lua")
MONTH_CARD_VIEW = Path("assets/src/GameMgr/Item/PurchaseViewMgr.lua")


def patch_world_map_crowns(source: str) -> str:
    anchor = "local starBoardResTable = {}"
    counter = """local function worldMapCrownCount(id, difficultyCount)
    local crowns = 0
    for index = 0, difficultyCount - 1 do
        crowns = math.max(crowns, AdvStarMgr.getStarNumByID(id + index * 10000))
    end
    return crowns
end"""
    original_loop = """        for i=1, starNum do
            CSResourceMgr.getNodeByName(sboard.res, "s"..i, sboard.tag):setVisible(true)
        end"""
    draw_loop = """        local crownCount = worldMapCrownCount(var.info, starMax)
        for i=1, AdvStarMgr.STAR_MAX do
            CSResourceMgr.getNodeByName(sboard.res, "s"..i, sboard.tag):setVisible(i <= crownCount)
        end"""
    boards = {
        "addSBoard(sbtn, starMax, var.id)": "addSBoard(sbtn, AdvStarMgr.STAR_MAX, var.id)",
        "CSResourceMgr.getCsbObj(starBoardResTable[starMax], var.id)":
            "CSResourceMgr.getCsbObj(starBoardResTable[AdvStarMgr.STAR_MAX], var.id)",
    }
    if source.count(anchor) != 1 or source.count(original_loop) != 2 or any(
        source.count(board) != 1 for board in boards
    ):
        raise ValueError("expected one World Map starboard constructor and refresh loop")
    source = source.replace(anchor, f"{anchor}\n\n{counter}")
    source = source.replace(original_loop, draw_loop)
    for old, new in boards.items():
        source = source.replace(old, new)
    return source


def patch_world_map_exploration(source: str) -> str:
    replacements = (
        ('    if #reqVec>0 then\n        NetInterface.send("GC_GetCharacterValues_Ack"',
         '''    if #reqVec>0 then
        local worldID = WorldMapMgr.curMapID
        local requested = {"exploration_stars_"..worldID}
        for _, key in ipairs(reqVec) do
            table.insert(requested, key)
        end
        NetInterface.send("GC_GetCharacterValues_Ack"'''),
        ("LoginSend.sendCG_GetCharacterValues_Req(reqVec)", "LoginSend.sendCG_GetCharacterValues_Req(requested)"),
        ("            local tmpInfo = {}", """            if WorldMapMgr.curMapID ~= worldID then return end
            WorldMapAwardsMgr.refresh()
            local tmpInfo = {}"""),
        ("local curNum, totalNum = TeamInfo.getLockInfo(WorldMapMgr.curMapID)",
         'local curNum = tonumber(CharInfo.get()["exploration_stars_"..WorldMapMgr.curMapID]) or 0'),
        ("            percent = (var-1)*50", """            local claimed = tonumber(CharInfo.get()[WorldMapAwardsMgr.MAPINFO_STR..info.id]) == 1
            CSResourceMgr.setButtonEnabledByNode(button, not claimed)
            if claimed then
                transition.stopTarget(button)
                button:setRotation(0)
                button:setOpacity(128)
                starNode:setOpacity(128)
            end
            percent = (var-1)*50"""),
        ("                    if vec.val then", "                    if tonumber(vec.val) == 1 then"),
        ("            boxVec[info.id][3] = false", """            boxVec[info.id][3] = false
            CSResourceMgr.setButtonEnabledByNode(button, true)"""),
    )
    for old, new in replacements:
        if source.count(old) != 1:
            raise ValueError(f"expected one World Map Exploration anchor: {old!r}")
        source = source.replace(old, new, 1)
    return source


def patch_gacha_rules(source: str) -> str:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "server"))
    from local_draw import PITY_LIMIT

    for banner in (1, 2):
        label = f"descLabel{banner}:setString"
        old = f'{label}("LOCAL PRIZE POOL")'
        new = f'{label}("TOP GRADE BY DRAW {PITY_LIMIT}")'
        if source.count(old) != 1:
            raise ValueError(f"expected one rule label for Pet banner {banner}")
        source = source.replace(old, new, 1)
    return source


def patch_adventure_goals(source: str) -> str:
    updates = {
        '    local tbl = cjson.decode(str)\n    if tbl["advID"]':
            '    local tbl = cjson.decode(str)\n    SearchingMapMgr.restoredGoals = tbl["restoredGoals"] or {}\n'
            '    if tbl["advID"]',
        '        SearchingMapMgr.GoalTable["goal"..i] = clone(tbl)':
            '''        local key = "goal"..i
        local restored = tonumber((SearchingMapMgr.restoredGoals or {})[i]) or 0
        if restored > 0 and tbl.goal > 0 then
            tbl.count = math.min(restored, tbl.goal)
            if tbl.count == tbl.goal then
                tbl.clear = true
                AdvStarMgr.setStarRecordByKey(key)
                AdvStarMgr.updateClearedStarNum(1)
            end
        end
        SearchingMapMgr.GoalTable[key] = clone(tbl)''',
    }
    for old, new in updates.items():
        if source.count(old) != 1:
            raise ValueError("expected one Adventure goal restoration anchor")
        source = source.replace(old, new, 1)
    return source


def patch_pet_education(source: str) -> str:
    updates = {
        "    local petHeight = BattleCANI.petbody.get(pokeID).headUD":
            "    local petBody = BattleCANI.petbody.get(pokeID)\n"
            "    local petHeight = tonumber(petBody and petBody.headUD) or 0",
        "if true == PetEducationMgr.getPetCanEvolution(petInfo) then":
            "if PetEducationMgr.getPetCanEvolution(petInfo, selectedEvolutionPetIndex) then",
        'CSResourceMgr.setLabelStringByNode(needResName, "superevo6")\n\t\tneedResName:setPositionX(needResName:getPositionX() + 100)':
            '''if petInfo.localSuperEvolutionRelationOptional == true then
            CSResourceMgr.setLabelStringByNode(needResName, "Materials (5-star main Pet)")
        else
            CSResourceMgr.setLabelStringByNode(needResName, "superevo6")
            needResName:setPositionX(needResName:getPositionX() + 100)
        end''',
        '            DialogBoxMgr.showSmallDialogBox(SceneMgr.getRunningScene, 2, "superevo4", function ()':
            '''            local optional = petInfo.localSuperEvolutionRelationOptional == true
            local confirmation = optional and "Super evolve using the displayed materials and Gold?" or "superevo4"
            DialogBoxMgr.showSmallDialogBox(SceneMgr.getRunningScene, 2, confirmation, function ()''',
        "                    if false == PetEducationMgr.checkIsFullYoke(petInfo) then":
            "                    if not optional and not PetEducationMgr.checkIsFullYoke(petInfo) then",
        "if true == PetEducationMgr.checkYokeHasEquipment(petInfo) then":
            "if not optional and PetEducationMgr.checkYokeHasEquipment(petInfo) then",
        "                    sendEvolution(true)":
            """                    if PetEducationMgr.getPetCanEvolution(petInfo, selectedEvolutionPetIndex) then
                        sendEvolution(true)
                    end""",
        "if yokeFiveStarInfo.star == 5 then":
            "if yokeFiveStarInfo and yokeFiveStarInfo.star == 5 then",
        "if PetEquipmentMgr.isPetEquiped(yokeEquipmentInfo) then":
            "if yokeEquipmentInfo and PetEquipmentMgr.isPetEquiped(yokeEquipmentInfo) then",
        '    CSResourceMgr.clickEventBindingByNode(btnLock, function ()\n        local function changeLockState()':
            '''    CSResourceMgr.clickEventBindingByNode(btnLock, function ()
        local route = evoInfo.PetEvoLevelInfoVec[selectedEvolutionPetIndex]
        if not PetEducationMgr.btnBodyLockState and ((tonumber(petInfo.skin) or 0) < 1 or
                PetEducationMgr.getEvolutionSkinID(petInfo, route.EvoRateInfoVec[1].newRace) == 0) then
            return
        end
        local function changeLockState()''',
        "bProtectSkin = PetEducationMgr.btnBodyLockState == false and 0 or 1":
            '''bProtectSkin = PetEducationMgr.btnBodyLockState == true and
                        (tonumber(petInfo.skin) or 0) > 0 and
                        PetEducationMgr.getEvolutionSkinID(petInfo,
                            evoInfo.PetEvoLevelInfoVec[selectedEvolutionPetIndex].EvoRateInfoVec[1].newRace) > 0
                        and 1 or 0''',
    }
    for old, new in updates.items():
        if source.count(old) != 1:
            raise ValueError(f"expected one Pet education anchor: {old}")
        source = source.replace(old, new, 1)
    return source


def patch_pet_evolution_eligibility(source: str) -> str:
    start = source.index("function PetEducationMgr.getPetCanEvolution(")
    end = source.index("function PetEducationMgr.showPetEvolutionChangeSkillUI(", start)
    return source[:start] + '''function PetEducationMgr.getPetCanEvolution(petInfo, selected)
    local evoInfo = PokemonInfo.getPetEvoInfoByID(petInfo.pokeID)
    if not evoInfo or (petInfo.yoke and petInfo.yoke.bindTo) then
        return false
    end
    for index, route in ipairs(evoInfo.PetEvoLevelInfoVec) do
        if (not selected or selected == index) and petInfo.level >= route.level then
            local super = route.EvoRateInfoVec[1].newRace >= 20000
            local qualifies = not super or (petInfo.star == 5 and (
                petInfo.localSuperEvolutionRelationOptional == true or (
                    PetEducationMgr.checkIsFullYoke(petInfo) and
                    not PetEducationMgr.checkYokeHasEquipment(petInfo))))
            if qualifies then
                for _, id in ipairs(route.stageCons) do
                    local item = ItemInfo.getConsumeElementInfoById(id)
                    local have = 0
                    if item.elementType == 1 then
                        have = CharInfo.getGCash()
                    elseif item.elementType == 2 then
                        have = CharInfo.getMCash()
                    elseif item.elementType == 3 then
                        have = ItemInfo.getCharItemNum(item.elementID)
                    end
                    if have < item.num then
                        qualifies = false
                        break
                    end
                end
                if qualifies then
                    return true
                end
            end
        end
    end
    return false
end

''' + source[end:]


def patch_capture_month_card(source: str) -> str:
    old = '''function PurchaseViewMgr.getMonthCardInfo()
    if #monthCardInfo > 0 then
        return true
    else
        return false
    end
end'''
    new = '''function PurchaseViewMgr.getMonthCardInfo()
    local now = CharInfo.getServerTime()
    for _, card in ipairs(monthCardInfo) do
        if card.endTime > now then
            return true
        end
    end
    return false
end'''
    if source.count(old) != 1:
        raise ValueError("expected one capture month card anchor")
    return source.replace(old, new, 1)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("decoded_lua/assets/src"))
    parser.add_argument("--output", type=Path, default=Path("dist/client_patch/assets/src"))
    parser.add_argument("--key", default="kyopkm")
    parser.add_argument("--sign", default="XXTEA")
    args = parser.parse_args()
    client_updates = {GACHA_VIEW: patch_gacha_rules, ADVENTURE_MAP: patch_adventure_goals,
                      PET_EDUCATION: patch_pet_education, PET_EVOLUTION_ELIGIBILITY: patch_pet_evolution_eligibility,
                      MONTH_CARD_VIEW: patch_capture_month_card}
    for rel in (*PATCHES, *client_updates):
        source = args.source / rel.relative_to("assets/src")
        text = source.read_text(encoding="utf-8")
        if rel in client_updates:
            try:
                text = client_updates[rel](text)
            except ValueError as exc:
                raise SystemExit(f"{rel}: {exc}") from exc
        else:
            old, new = PATCHES[rel]
            if text.count(old) == 1:
                text = text.replace(old, new, 1)
            elif not (rel == SERVER_IP and 'local http = "http://192.168.240.1:8080"' in text
                      and 'local gameServerAddress = {{"192.168.240.1", 5568}}' in text):
                raise SystemExit(f"expected one patch anchor in {rel}; found {text.count(old)}")
        target = args.output / rel.relative_to("assets/src")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(args.sign.encode() + encrypt(text.encode("utf-8"), args.key.encode()))
        print(f"wrote {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

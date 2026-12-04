local worldMapPath, starsPath = ...
local masks = {}
AdventureInfo = {
    getFinishedByID = function(id) return {star = masks[id] or 0} end,
    getAdventureInfoByID = function(id) return {diffcultType = 3} end,
}
PlayerAnimeMgr = {}
UserSettings = {get = function() return nil end}
WorldMapInfo = {getSearchInfoByID = function() return {{id = 56, info = 17}} end}
local board, visible = {res = "board", tag = 56}, {}
CSResourceMgr = {
    getCsbObj = function(path, id)
        if id then assert(path == "Map/WorldMap/StarBoard3.csb" and id == 56) end
        return board
    end,
    getNodeByName = function(res, key, tag)
        assert(res == board.res and tag == board.tag)
        return {setVisible = function(_, state) visible[key] = state end}
    end,
}

AdvStarMgr = dofile(starsPath)
local world = dofile(worldMapPath)
world.Init()
local function verify(normal, elite, hero, expected)
    masks = {[17] = normal, [10017] = elite, [20017] = hero}
    world.refreshAdventureStars()
    for index = 1, 3 do
        assert(visible["s" .. index] == (index <= expected))
    end
end

verify(15, 0, 0, 3)
verify(9, 10, 12, 1)
verify(8, 13, 0, 2)
verify(8, 8, 8, 0)
assert(AdvStarMgr.getWorldMapStarNum(17) == 3)

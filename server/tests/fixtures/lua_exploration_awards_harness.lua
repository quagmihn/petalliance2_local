local awardsPath = ...
local values, labels, nodes = {exploration_stars_2 = 16, msa_4 = 0}, {}, {}
local keys, refreshCallback
WorldMapMgr = {curMapID = 2}
CharInfo = {get = function() return values end}
AdventureInfo = {getMapStarAwarByMapID = function(world)
    assert(world == 2)
    return {{id = 4, needStar = 9}, {id = 5, needStar = 18}, {id = 6, needStar = 27}}
end}
package.preload["src.Net.Send.LoginSend"] = function()
    return {sendCG_GetCharacterValues_Req = function(requested) keys = requested end}
end
NetInterface = {send = function(name, send, callback)
    assert(name == "GC_GetCharacterValues_Ack")
    send()
    refreshCallback = callback
end}
CSResourceMgr = {
    getCsbObj = function() return true end,
    getNodeByName = function(_, name)
        if not nodes[name] then
            nodes[name] = {
                setOpacity = function(self, value) self.opacity = value end,
                setRotation = function() end,
                hide = function() end,
                runAction = function() end,
            }
        end
        return nodes[name]
    end,
    setButtonEnabledByNode = function(node, enabled) node.enabled = enabled end,
    setLabelString = function(_, key, value) labels[key] = value end,
    setButtonTextureByNode = function() end,
    clickEventBindingByNode = function() end,
    playAllFrame = function() end,
}
CocosModuleMgr = {setLoadingBarPercent = function() end}
transition = {stopTarget = function() end, sequence = function() end}
cc = {RotateBy = {create = function() return {} end}, RepeatForever = {create = function() end}}

local awards = dofile(awardsPath)
awards.Init()
awards.setRequestVec({"msa_4", "msa_5", "msa_6"})
awards.requestData()
assert(table.concat(keys, ",") == "exploration_stars_2,msa_4,msa_5,msa_6")
refreshCallback()
assert(labels.t1 == "9/9" and labels.t2 == "16/18" and labels.t3 == "16/27")
assert(nodes.b1.enabled and nodes.b1.opacity == 255)

values.msa_4 = 1
values.exploration_stars_2 = 27
awards.refresh()
assert(not nodes.b1.enabled and nodes.b1.opacity == 128)
assert(nodes.b2.enabled and nodes.b3.enabled)
assert(labels.t2 == "18/18" and labels.t3 == "27/27")

WorldMapMgr.curMapID = 3
refreshCallback()

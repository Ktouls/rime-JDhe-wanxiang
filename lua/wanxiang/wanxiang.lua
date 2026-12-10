-- 精简 wanxiang 兼容层：只提供 context_reorder.lua 所需的最小接口
local M = {}

M.RIME_PROCESS_RESULTS = {
    kRejected = 0,
    kAccepted = 1,
    kNoop = 2,
}

function M.is_special_mode(context)
    if not context or not context.composition or context.composition:empty() then
        return false
    end
    local seg = context.composition:back()
    if not seg then return false end
    return seg:has_tag("number") or seg:has_tag("unicode") or
           seg:has_tag("punct") or seg:has_tag("calculator") or
           seg:has_tag("shijian") or seg:has_tag("super_symbol")
end

function M.get_input_method_type(env)
    -- 简单鹤是音形方案，非 t9
    return "pinyin"
end

return M

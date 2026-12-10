# 中/英切换方案：Control+Shift+E 在 jde（简单鹤）与 english（英文）之间切换
function switch_processor:process(key, env)
  if key:is_release() then return true end
  if key:repr() == "Control+Shift+E" then
    local schema = env.engine.schema
    local name = schema:schema_id()
    local target = name == "jde" and "english" or "jde"
    env.engine:switch_schema(target)
    return env.kAccepted
  end
  return true
end

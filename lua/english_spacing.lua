-- 英文候选自动空格（智能模式）
-- 上一次提交以英文字母结尾时，给当前英文候选加前导空格。
-- 支持纯单词(hello)、带空格词组(hello world)、带撇词(he'll) 和切分候选文本。
local M = {}

local function is_word(text)
  -- 允许英文字母、空格、撇号组成的词组（覆盖切分候选 "hello world"）
  return text ~= nil and text:match("^[A-Za-z][A-Za-z ']*$") ~= nil
end

local function ends_with_letter(text)
  return text ~= nil and text:match("[A-Za-z]$") ~= nil
end

function M.func(input, env)
  local ctx = env.engine.context
  local prefix = ""
  if ctx:get_option("english_spacing") then
    local last = ctx.commit_history:back()
    if last and ends_with_letter(last.text) then
      prefix = " "
    end
  end
  for cand in input:iter() do
    if prefix ~= "" and is_word(cand.text) then
      yield(ShadowCandidate(cand, cand.type, prefix .. cand.text, cand.comment))
    else
      yield(cand)
    end
  end
end

return M

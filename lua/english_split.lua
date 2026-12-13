-- 英文连写自动切分（纯 Lua，词频表 en_freq.lua）
-- 连写英文(helloworld) → DP 切成 "hello world" 置顶。
-- 前导空格由 english_spacing.lua 统一负责（已支持带空格的词组候选）。
-- switches: - { name: english_split, reset: 1, states: [ 切分关, 切分开 ] }
-- filters:  - lua_filter@*english_spacing
--           - lua_filter@*english_split

local M = {}
local W = require("en_freq")
local MAX_WORD = 20
local MIN_INPUT = 4
local NEG = -1e18

local function is_letters(s)
  return type(s) == "string" and s:match("^[A-Za-z]+$") ~= nil
end

local function dp_split(s)
  local lower = s:lower()
  local n = #lower
  local score, prev = {}, {}
  for i = 0, n do score[i] = NEG; prev[i] = -1 end
  score[0] = 0
  for i = 0, n - 1 do
    if score[i] > NEG then
      for j = i + 1, math.min(i + MAX_WORD, n) do
        local w = lower:sub(i + 1, j)
        local len = j - i
        local f = W[w]
        local g
        if f then
          g = math.log(f / 999) + len * 1.5
          if len == 1 and w ~= "a" and w ~= "i" and w ~= "t" and w ~= "s" then g = g - 2 end
        else
          g = -len * 2.0
        end
        local ns = score[i] + g
        if ns > score[j] then score[j] = ns; prev[j] = i end
      end
    end
  end
  if prev[n] < 0 or score[n] <= NEG then return nil end
  local parts, j = {}, n
  while j > 0 do
    local i = prev[j]
    if i < 0 then return nil end
    table.insert(parts, 1, s:sub(i + 1, j))
    j = i
  end
  return parts
end

function M.init(env) env.cache = {} end
function M.fini(env) env.cache = nil end

function M.func(input, env)
  local ctx = env.engine.context
  local enabled = ctx:get_option("english_split")
  local raw = ctx.input
  local cands = {}
  for cand in input:iter() do cands[#cands + 1] = cand end

  if enabled ~= false and is_letters(raw) and #raw >= MIN_INPUT and W[raw:lower()] == nil then
    local parts = env.cache[raw]
    if parts == nil then
      parts = dp_split(raw)
      env.cache[raw] = parts or false
    end
    if type(parts) == "table" and #parts > 1 then
      local joined = table.concat(parts, " ")
      if joined ~= raw then
        yield(Candidate("sentence", 0, #raw, joined, " ✂"))
      end
    end
  end
  for _, cand in ipairs(cands) do yield(cand) end
end

return M

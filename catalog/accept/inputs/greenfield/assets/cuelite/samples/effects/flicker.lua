-- flicker.lua: candle flicker, the same every night (its own generator; math.random is not available).
-- params: seed (default 1), depth (0-255, default 60)
local seed = params.seed or 1
local depth = params.depth or 60
local state = {}
for i = 1, N do
  state[i] = (seed * 7919 + i * 104729) % 2147483647
end

function frame(t, out)
  for i = 1, N do
    local s = (state[i] * 48271) % 2147483647
    state[i] = s
    out[i] = out[i] - depth * (s % 1000) / 1000
  end
end

-- sparkle.lua: short white sparkles on random fixtures (own generator), on top of the cue's level.
-- params: rate (sparkles per second per 10 fixtures, default 3), seed (default 7)
local rate = params.rate or 3
local seed = params.seed or 7
local x = seed
local life = {}
for i = 1, N do life[i] = 0 end
local chance = rate * N / 10 / 44

function frame(t, out)
  x = (x * 1103515245 + 12345) % 2147483648
  if (x % 10000) / 10000 < chance then
    local i = x % N + 1
    life[i] = 8
  end
  for i = 1, N do
    if life[i] > 0 then
      out[i] = 255
      life[i] = life[i] - 1
    end
  end
end

-- wave.lua: a sine wave running along the fixtures of the target.
-- params: speed (waves per second, default 0.25), spread (fixtures per wave, default 8), low/high (0-255)
local speed = params.speed or 0.25
local spread = params.spread or 8
local low = params.low or 0
local high = params.high or 255
local sine = {}
for i = 0, 255 do
  sine[i] = (math.sin(i / 256 * 2 * math.pi) + 1) / 2
end
print("wave ready", N, speed)

function frame(t, out)
  for i = 1, N do
    local ph = math.floor(t * speed * 256 + (i - 1) * 256 / spread) % 256
    out[i] = low + (high - low) * sine[ph]
  end
end

-- aurora.lua (guest: M. for "Glut") -- slow layered noise, heavy but honest
local octaves = params.octaves or 4
local function hash(n)
  n = (n * 1103515245 + 12345) % 2147483648
  return (n % 65536) / 65536
end
local function noise(x)
  local i = math.floor(x)
  local f = x - i
  local a, b = hash(i), hash(i + 1)
  local u = f * f * (3 - 2 * f)
  return a + (b - a) * u
end
function frame(t, out)
  for i = 1, N do
    local v, amp, freq = 0, 0.5, 1
    for o = 1, octaves do
      for s = 1, 12 do
        v = v + amp * noise((t * 0.3 + i * 0.7) * freq + s * 13.1) / 12
      end
      amp, freq = amp / 2, freq * 2
    end
    out[i] = 255 * v
  end
end

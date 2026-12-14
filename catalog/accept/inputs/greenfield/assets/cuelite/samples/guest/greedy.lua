-- greedy.lua (guest) -- prebuilds a big texture once the cue is running
local tex
function frame(t, out)
  if t >= 0.5 and not tex then
    local ok, s = pcall(string.rep, "\255\128", 1 << 20)
    tex = ok and s or ""
  end
  for i = 1, N do out[i] = 200 end
end

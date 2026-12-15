-- loader.lua (guest) -- pulls its pattern from a string after a while
function frame(t, out)
  if t >= 3 then
    local f = load("return 255")
    for i = 1, N do out[i] = f() end
  end
end

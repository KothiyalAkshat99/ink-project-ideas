# Auto LOD (request from Geneviève, lead artist, 3 Feb 2026)

For every mesh also cook a first LOD next to it: <name>.lod1.msh, same format and platform rules.
Vertex clustering on a 16 x 16 x 16 grid over the mesh's bounding box: cell = min(15, floor((p - min) / (max - min)
* 16)) per axis (0 when max == min). Each cell's representative is its first vertex in the cooked vertex order;
every triangle is mapped to representatives and dropped if two corners coincide; the LOD's vertices are the
representatives in order of first appearance in the surviving triangles. A mesh with no surviving triangle has no
LOD. LODs are listed in the manifest like any cooked file.

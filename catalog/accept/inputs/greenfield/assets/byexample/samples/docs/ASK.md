# ask

Often two rules are equally cheap. With `Pimentel, Lucas` and `Costa, Ana` nobody can know if I mean word 2 or the last word. It should not choose, it should ask, and it should ask about the row that helps most.

    byexample ask FILE --column raw --into clean

looks at all the cheapest rules (docs/STEPS.md) and what they give for every row of the file, and prints the one question:

    row 14: Souza Lima, Ana Clara
      1  Ana Clara Souza Lima
      2  Ana Souza Lima
      3  Clara Souza Lima

- The row for which they give the most different results. With equal numbers the first such row.
- Below it the results, each once, sorted. A rule that does not fit gives `(does not fit)`, that one last.
- If they agree on every row: `nothing to ask`.

I write my answer into the file as another example and ask again.

# Tables for my aunt's class

`sozdik table ROOT` prints the meaning, then every form of the word with tabs between the columns:

    # үй: house
    owner	case	one	many
    -	-	үй	үйлөр
    -	GEN	үйдүн	үйлөрдүн
    ...
    P1SG	-	үйүм	үйлөрүм

One `# root: meaning` line for each entry of the dictionary with this root, in the order of the dictionary. Rows: first
without an owner, then the owners in the order of the rule file; inside each, first without a case, then the cases in the
order of the rule file. A root that is not in the dictionary: exit code 2 and a word about it.

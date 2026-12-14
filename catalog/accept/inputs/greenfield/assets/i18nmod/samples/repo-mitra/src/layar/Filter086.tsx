// mitra-app Filter086
import { t as tr } from '@kedai/lang';

export function Filter086(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{tr('mitra.summary.title')}</h1>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}


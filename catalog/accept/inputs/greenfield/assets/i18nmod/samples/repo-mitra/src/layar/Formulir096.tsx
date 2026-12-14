// mitra-app Formulir096
import { t as tr } from '@kedai/lang';

export function Formulir096(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{tr('mitra.header.title')}</h1>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}


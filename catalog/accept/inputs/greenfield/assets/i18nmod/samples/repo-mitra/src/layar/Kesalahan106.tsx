// mitra-app Kesalahan106
import { t as tr } from '@kedai/lang';

export function Kesalahan106(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{tr('mitra.form.caption')}</h1>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}


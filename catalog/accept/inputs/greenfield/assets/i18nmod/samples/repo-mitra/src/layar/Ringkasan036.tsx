// mitra-app Ringkasan036
import { t as tr } from '@kedai/lang';

export function Ringkasan036(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{tr('mitra.summary.note')}</h1>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}


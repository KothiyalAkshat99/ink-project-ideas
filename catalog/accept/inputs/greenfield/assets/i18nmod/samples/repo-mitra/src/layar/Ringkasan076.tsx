// mitra-app Ringkasan076
import { t as tr } from '@kedai/lang';

export function Ringkasan076(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{tr('mitra.summary.subtitle')}</h1>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}


// mitra-app Catatan056
import { t as tr } from '@kedai/lang';

export function Catatan056(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{tr('mitra.summary.label')}</h1>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}


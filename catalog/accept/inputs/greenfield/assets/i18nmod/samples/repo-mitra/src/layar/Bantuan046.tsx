// mitra-app Bantuan046
import { t as tr } from '@kedai/lang';

export function Bantuan046(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{tr('mitra.empty.subtitle')}</h1>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}


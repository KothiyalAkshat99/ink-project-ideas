// mitra-app Dialog066
import { t as tr } from '@kedai/lang';

export function Dialog066(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{tr('mitra.detail.action')}</h1>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}


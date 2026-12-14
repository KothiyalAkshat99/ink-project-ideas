// mitra-app Tombol006
import { t as tr } from '@kedai/lang';

export function Tombol006(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{tr('mitra.detail.label')}</h1>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}


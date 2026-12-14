// mitra-app Pilihan116
import { t as tr } from '@kedai/lang';

export function Pilihan116(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{tr('mitra.banner.label')}</h1>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}


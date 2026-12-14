// mitra-app Bantuan012
import { t, tp } from '@kedai/lang';

export function Bantuan012(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{t('mitra.list.note')}</h1>
      <p>{tp('mitra.count.orders', props.total)}</p>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}


// mitra-app Ringkasan042
import { t, tp } from '@kedai/lang';

export function Ringkasan042(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{t('mitra.footer.note')}</h1>
      <p>{tp('mitra.count.orders', props.total)}</p>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}


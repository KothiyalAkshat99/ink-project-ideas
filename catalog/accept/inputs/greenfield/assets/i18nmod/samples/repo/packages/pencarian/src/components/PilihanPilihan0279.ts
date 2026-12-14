// pencarian/components/PilihanPilihan0279.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanPilihan0279(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pencarian.count.stores', items.length));
  lines.push(t('pencarian.footer.subtitle'));
  lines.push(t('pencarian.form.label', { amount: fmtRp(total) }));
  lines.push(t("pencarian.form.caption", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pencarian.count.stores',
      items.length,
    ),
  );
  lines.push(t("pencarian.error.help"));
  lines.push(tracker.t('klik'));
  return lines;
}


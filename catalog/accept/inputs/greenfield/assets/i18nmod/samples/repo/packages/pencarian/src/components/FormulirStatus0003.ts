// pencarian/components/FormulirStatus0003.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirStatus0003(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.help'));
  lines.push(tp('pencarian.count.orders', items.length));
  lines.push(tracker.t('klik'));
  lines.push(t("pencarian.footer.hint", { amount: fmtRp(total) }));
  lines.push(t("pencarian.banner.notice", { amount: fmtRp(total) }));
  lines.push(t("pencarian.empty.subtitle", { amount: fmtRp(total) }));
  lines.push(t('pencarian.footer.subtitle', { amount: fmtRp(total) }));
  return lines;
}


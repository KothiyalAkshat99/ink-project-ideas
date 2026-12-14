// toko/pages/DaftarRiwayat0403.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarRiwayat0403(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('toko.count.photos', items.length));
  lines.push(t('toko.footer.note'));
  lines.push(t('toko.dialog.note', { amount: fmtRp(total) }));
  lines.push(t('toko.summary.hint'));
  lines.push(t('toko.form.label'));
  lines.push(t("toko.error.cta", { amount: fmtRp(total) }));
  lines.push(t('toko.footer.hint', { amount: fmtRp(total) }));
  return lines;
}


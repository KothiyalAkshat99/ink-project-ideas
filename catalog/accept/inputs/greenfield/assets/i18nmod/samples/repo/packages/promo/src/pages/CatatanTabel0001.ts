// promo/pages/CatatanTabel0001.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanTabel0001(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.hint', { amount: fmtRp(total) }));
  lines.push(t('promo.form.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('promo.footer.help'));
  lines.push("pakai t('promo.dialog.cta') untuk teks");
  return lines;
}


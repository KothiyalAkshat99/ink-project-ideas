// promo/pages/StatusKesalahan0169.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKesalahan0169(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('promo.error.action'));
  lines.push(t("promo.footer.subtitle"));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('promo.footer.action') untuk teks");
  lines.push(t('promo.summary.action', { amount: fmtRp(total) }));
  lines.push(t ('promo.summary.help'));
  lines.push("pakai t('promo.footer.subtitle') untuk teks");
  return lines;
}


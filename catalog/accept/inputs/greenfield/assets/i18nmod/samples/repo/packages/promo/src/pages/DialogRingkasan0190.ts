// promo/pages/DialogRingkasan0190.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogRingkasan0190(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.banner.caption'));
  lines.push("pakai t('promo.banner.action') untuk teks");
  lines.push(t('promo.summary.title'));
  lines.push(t('promo.summary.help'));
  lines.push(t('promo.summary.caption'));
  lines.push(t('promo.detail.subtitle'));
  lines.push(tracker.t('klik'));
  return lines;
}


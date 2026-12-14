// toko/utils/BantuanPanel0494.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanPanel0494(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("toko.summary.subtitle"));
  lines.push(t('toko.dialog.label', { amount: fmtRp(total) }));
  lines.push(t('toko.error.label'));
  lines.push(t('toko.error.action'));
  lines.push("pakai t('toko.dialog.help') untuk teks");
  lines.push("pakai t('toko.dialog.help') untuk teks");
  return lines;
}


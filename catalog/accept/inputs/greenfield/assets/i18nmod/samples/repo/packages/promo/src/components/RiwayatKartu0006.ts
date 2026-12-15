// promo/components/RiwayatKartu0006.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKartu0006(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.help'));
  lines.push("pakai t('promo.banner.label') untuk teks");
  lines.push(t("promo.list.cta"));
  lines.push(t('promo.dialog.action'));
  lines.push("pakai t('promo.dialog.note') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('promo.dialog.cta'));
  return lines;
}


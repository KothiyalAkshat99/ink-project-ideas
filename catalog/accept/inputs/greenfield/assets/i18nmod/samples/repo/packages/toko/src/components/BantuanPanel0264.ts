// toko/components/BantuanPanel0264.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanPanel0264(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push("pakai t('toko.header.notice') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('toko.summary.subtitle'));
  lines.push(t("toko.dialog.caption", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'toko.count.reviews',
      items.length,
    ),
  );
  return lines;
}


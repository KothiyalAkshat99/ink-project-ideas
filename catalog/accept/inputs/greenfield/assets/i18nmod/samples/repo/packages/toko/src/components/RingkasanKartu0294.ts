// toko/components/RingkasanKartu0294.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKartu0294(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'toko.count.photos',
      items.length,
    ),
  );
  lines.push(t('toko.dialog.action'));
  lines.push(t("toko.summary.label"));
  lines.push("pakai t('toko.error.label') untuk teks");
  lines.push(t('toko.empty.subtitle'));
  return lines;
}


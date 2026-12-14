// toko/pages/RiwayatFormulir0151.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatFormulir0151(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "toko.count.items",
      items.length,
    ),
  );
  lines.push("pakai t('toko.header.note') untuk teks");
  lines.push(t('toko.list.label'));
  lines.push(t ("toko.error.label"));
  lines.push(t('toko.dialog.action'));
  return lines;
}


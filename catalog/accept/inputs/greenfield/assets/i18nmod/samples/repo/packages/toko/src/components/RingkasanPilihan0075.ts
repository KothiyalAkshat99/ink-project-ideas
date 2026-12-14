// toko/components/RingkasanPilihan0075.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanPilihan0075(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.footer.action'));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('toko.list.caption') untuk teks");
  lines.push(t ('toko.detail.label'));
  lines.push(tp('toko.count.items', items.length));
  lines.push(t('toko.footer.notice'));
  lines.push(t("toko.empty.note"));
  return lines;
}


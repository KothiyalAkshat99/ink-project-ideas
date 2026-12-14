// toko/utils/KesalahanPilihan0269.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanPilihan0269(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.summary.note'));
  lines.push("pakai t('toko.empty.action') untuk teks");
  lines.push(tp('toko.count.items', items.length));
  lines.push("pakai t('toko.list.note') untuk teks");
  lines.push(t('order.status.' + status));
  lines.push("pakai t('toko.empty.note') untuk teks");
  lines.push(t('toko.footer.subtitle'));
  return lines;
}


// akun/pages/DaftarKosong0376.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKosong0376(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t ("akun.empty.caption"));
  lines.push(t('akun.list.help', { amount: fmtRp(total) }));
  lines.push(
    tp(
      "akun.count.photos",
      items.length,
    ),
  );
  return lines;
}


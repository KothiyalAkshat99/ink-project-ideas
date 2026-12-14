// ulasan/pages/KesalahanInfo0484.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanInfo0484(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.list.cta'));
  lines.push("pakai t('ulasan.footer.help') untuk teks");
  lines.push(tracker.t('klik'));
  return lines;
}


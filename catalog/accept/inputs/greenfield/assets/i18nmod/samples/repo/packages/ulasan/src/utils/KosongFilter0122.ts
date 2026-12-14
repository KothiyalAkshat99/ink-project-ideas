// ulasan/utils/KosongFilter0122.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongFilter0122(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.footer.help') untuk teks");
  lines.push(t('ulasan.summary.caption'));
  lines.push(t('ulasan.banner.notice'));
  return lines;
}


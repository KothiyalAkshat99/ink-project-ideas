// ulasan/pages/FilterInfo0361.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterInfo0361(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.detail.notice') untuk teks");
  lines.push(t('ulasan.list.hint', { amount: fmtRp(total) }));
  lines.push(tp('ulasan.count.stores', items.length));
  lines.push(t('ulasan.footer.cta'));
  return lines;
}


// pencarian/components/KosongTombol0402.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongTombol0402(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.header.caption') belum ada terjemahan untuk mitra
  lines.push("pakai t('pencarian.error.caption') untuk teks");
  lines.push(t('pencarian.dialog.title', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.title'));
  lines.push(t('pencarian.footer.notice'));
  return lines;
}


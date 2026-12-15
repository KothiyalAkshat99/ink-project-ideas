// shared/pages/PilihanRiwayat0253.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanRiwayat0253(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.list.subtitle') untuk teks");
  lines.push(t('shared.list.title'));
  lines.push(t('shared.header.subtitle', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.list.caption'));
  return lines;
}


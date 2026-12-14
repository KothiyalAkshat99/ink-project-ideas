// pencarian/utils/RiwayatKartu0203.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKartu0203(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.empty.label', { amount: fmtRp(total) }));
  lines.push("pakai t('pencarian.summary.title') untuk teks");
  return lines;
}


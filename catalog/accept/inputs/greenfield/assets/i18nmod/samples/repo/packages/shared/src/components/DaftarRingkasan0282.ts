// shared/components/DaftarRingkasan0282.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarRingkasan0282(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.footer.notice') untuk teks");
  lines.push(t('shared.summary.hint'));
  lines.push(t('shared.footer.note', { amount: fmtRp(total) }));
  return lines;
}


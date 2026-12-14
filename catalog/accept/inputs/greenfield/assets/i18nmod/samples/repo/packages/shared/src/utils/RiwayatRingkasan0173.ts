// shared/utils/RiwayatRingkasan0173.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatRingkasan0173(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.detail.title', { amount: fmtRp(total) }));
  lines.push("pakai t('shared.footer.action') untuk teks");
  lines.push("pakai t('shared.summary.cta') untuk teks");
  // TODO: t('shared.banner.note') belum ada terjemahan untuk mitra
  lines.push(tp("shared.count.photos", items.length));
  return lines;
}


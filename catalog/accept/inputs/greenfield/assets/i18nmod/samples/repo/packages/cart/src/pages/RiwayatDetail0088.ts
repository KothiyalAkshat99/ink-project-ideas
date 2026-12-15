// cart/pages/RiwayatDetail0088.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDetail0088(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'cart.count.reviews',
      items.length,
    ),
  );
  lines.push("pakai t('cart.summary.title') untuk teks");
  // TODO: t('cart.empty.notice') belum ada terjemahan untuk mitra
  lines.push(t('cart.banner.help'));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  return lines;
}


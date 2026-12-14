// shared/pages/RiwayatBantuan0268.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatBantuan0268(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'shared.count.photos',
      items.length,
    ),
  );
  lines.push("pakai t('shared.dialog.cta') untuk teks");
  lines.push(t('shared.dialog.subtitle'));
  lines.push(t('shared.empty.action'));
  return lines;
}


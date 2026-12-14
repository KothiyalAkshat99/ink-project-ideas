// shared/utils/DaftarDialog0491.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDialog0491(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'shared.count.vouchers',
      items.length,
    ),
  );
  lines.push("pakai t('shared.header.cta') untuk teks");
  lines.push("pakai t('shared.empty.hint') untuk teks");
  lines.push(t('shared.header.note'));
  lines.push(t('shared.list.title'));
  lines.push(t ('shared.dialog.note'));
  return lines;
}


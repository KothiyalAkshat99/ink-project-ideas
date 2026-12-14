// akun/pages/DaftarRiwayat0166.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarRiwayat0166(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("akun.summary.title"));
  lines.push(t('akun.list.hint'));
  lines.push(t('akun.footer.note'));
  lines.push(
    tp(
      'akun.count.reviews',
      items.length,
    ),
  );
  return lines;
}


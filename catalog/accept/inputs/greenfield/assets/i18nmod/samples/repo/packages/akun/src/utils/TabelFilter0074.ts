// akun/utils/TabelFilter0074.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelFilter0074(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.form.caption') belum ada terjemahan untuk mitra
  lines.push("pakai t('akun.banner.help') untuk teks");
  lines.push(
    tp(
      'akun.count.stores',
      items.length,
    ),
  );
  return lines;
}


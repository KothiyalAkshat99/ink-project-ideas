// akun/pages/DaftarKartu0325.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKartu0325(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.error.cta'));
  lines.push(
    tp(
      'akun.count.reviews',
      items.length,
    ),
  );
  lines.push(t('akun.list.notice'));
  lines.push(t("akun.header.title"));
  return lines;
}


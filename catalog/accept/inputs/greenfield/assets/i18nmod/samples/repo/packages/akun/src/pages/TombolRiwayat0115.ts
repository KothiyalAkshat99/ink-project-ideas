// akun/pages/TombolRiwayat0115.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRiwayat0115(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.detail.hint', { amount: fmtRp(total) }));
  lines.push(t("akun.empty.hint"));
  lines.push(
    tp(
      'akun.count.vouchers',
      items.length,
    ),
  );
  return lines;
}


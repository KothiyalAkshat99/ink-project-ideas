// akun/components/PilihanKesalahan0189.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKesalahan0189(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.error.hint', { amount: fmtRp(total) }));
  lines.push(t('akun.detail.note', { amount: fmtRp(total) }));
  lines.push(t("akun.empty.help"));
  lines.push(t('akun.empty.help', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'akun.count.orders',
      items.length,
    ),
  );
  lines.push(t('akun.list.subtitle', { amount: fmtRp(total) }));
  return lines;
}


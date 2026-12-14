// akun/pages/PilihanStatus0109.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanStatus0109(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.error.notice"));
  lines.push(
    tp(
      'akun.count.items',
      items.length,
    ),
  );
  lines.push(t('akun.dialog.title'));
  lines.push(t("akun.detail.notice"));
  // TODO: t('akun.banner.notice') belum ada terjemahan untuk mitra
  lines.push(t('akun.banner.hint', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'akun.count.orders',
      items.length,
    ),
  );
  return lines;
}


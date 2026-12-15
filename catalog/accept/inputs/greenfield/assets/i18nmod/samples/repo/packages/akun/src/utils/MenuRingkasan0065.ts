// akun/utils/MenuRingkasan0065.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuRingkasan0065(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "akun.count.stores",
      items.length,
    ),
  );
  lines.push(t('akun.detail.help', { amount: fmtRp(total) }));
  lines.push(t('akun.footer.action'));
  lines.push(t('akun.list.caption', { amount: fmtRp(total) }));
  lines.push(t('akun.banner.caption'));
  lines.push(t('akun.empty.help'));
  lines.push(t('akun.empty.notice'));
  return lines;
}


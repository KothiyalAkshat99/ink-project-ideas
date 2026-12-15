// akun/utils/CatatanPilihan0068.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanPilihan0068(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.cta'));
  lines.push(t('akun.dialog.cta'));
  lines.push(t("akun.banner.notice"));
  lines.push(tp('akun.count.stores', items.length));
  lines.push(t('akun.list.caption'));
  lines.push(t('akun.footer.action'));
  lines.push(t('akun.banner.hint', { amount: fmtRp(total) }));
  return lines;
}


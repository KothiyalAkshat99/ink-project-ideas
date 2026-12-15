// akun/components/BannerTabel0312.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerTabel0312(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.empty.title", { amount: fmtRp(total) }));
  lines.push(t('akun.empty.caption'));
  // TODO: t('akun.form.title') belum ada terjemahan untuk mitra
  lines.push(t("akun.form.subtitle", { amount: fmtRp(total) }));
  lines.push(t("akun.list.hint", { amount: fmtRp(total) }));
  return lines;
}


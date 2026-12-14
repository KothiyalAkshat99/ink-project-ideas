// akun/components/BannerDetail0468.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDetail0468(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.error.cta"));
  lines.push(t ('akun.banner.caption'));
  lines.push(t('akun.error.caption', { amount: fmtRp(total) }));
  lines.push(t('akun.footer.subtitle'));
  return lines;
}


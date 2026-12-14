// akun/pages/FormulirBantuan0274.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirBantuan0274(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.summary.title', { amount: fmtRp(total) }));
  // TODO: t('akun.footer.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("akun.banner.hint"));
  lines.push(t('akun.list.title'));
  return lines;
}


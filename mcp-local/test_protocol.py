    for proof in [True,False]:
        b=dict(CONF)
        if not proof:b.pop('proofFile')
        await run_case('first rechecks proof '+str(proof),'first_at',{'hash':H,'height':965906},[item('/functions/v1FirstAt',CONF),item('/functions/v1Verify',b)],data_check(lambda x,p=proof:eq(x['citable'],p)))
    wrong_hash = {**CONF,'hash':'f'*64}
    await run_case('first response hash mismatch refuses','first_at',{'hash':H,'height':965906},[item('/functions/v1FirstAt',wrong_hash),item('/functions/v1Verify',CONF)],data_check(lambda x:eq(x['citable'],False)))
